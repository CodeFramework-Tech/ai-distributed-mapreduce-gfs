sudo apt update && sudo apt install spice-vdagent spice-webdavd -y
ip a
echo "nameserver 8.8.8.8" | sudo tee /etc/resolv.conf > /dev/null
ping -c 3 google.com
sudo apt update && sudo apt install ffmpeg -y
python3 master_node_3.py
cd /run/user/1000/gvfs/spice-webdav:host=127.0.0.1,port=9843/
sudo mkdir -p /mnt/mac_share && sudo mount -t davfs http://127.0.0.1:9843/ /mnt/mac_share
sudo apt update && sudo apt install davfs2 -y
sudo mount -t davfs http://127.0.0.1:9843/ /mnt/mac_share
cp /mnt/mac_share/master_node_3.py ~/
cp /mnt/mac_share/config_3.json ~/
cp /mnt/mac_share/traffic_video.mp4 ~/
nano config.json
nano master_node.py
nano worker_node.py
sudo fuser -k 5001/tcp 5002/tcp
python3 master_node.py
nano master_node.py
nano worker_node.py
nano config.json
nano master_node.py
nano /home/master/worker_node.py
nano worker_node.py
find ~ -name "worker_node.py"
nano worker_node.py
python3 master_node.py
nano /home/master/worker_node.py
sudo fuser -k 5001/tcp 5002/tcp
python3 master_node.py
python3 worker_node.py 5002
python3 master_node.py 
nano
